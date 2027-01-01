import pytest
import requests

from dataverse.dataset import Dataset
from dataverse.dataverse import Dataverse
from dataverse.exceptions import MethodNotAllowedError, OperationFailedError


class Connection(object):
    auth = None


@pytest.mark.parametrize('status', [403, 500, 202, 405, 204])
def test_delete_dataset_state(monkeypatch, status):
    collection = Dataverse(Connection(), {})
    dataset = Dataset(title='Example', dataverse=collection,
                      edit_uri='https://example.org/study')
    statement = '<feed><category term="latestVersionState">DRAFT</category></feed>'
    monkeypatch.setattr(dataset, 'get_statement', lambda refresh=False: statement)
    refreshed = []
    monkeypatch.setattr(collection, 'get_collection_info',
                        lambda refresh=False: refreshed.append(refresh))
    responses = [status, 204]

    def delete(url, **kwargs):
        assert url == dataset.edit_uri
        response = requests.Response()
        response.status_code = responses.pop(0)
        return response

    monkeypatch.setattr(requests, 'delete', delete)
    if status != 204:
        error = MethodNotAllowedError if status == 405 else OperationFailedError
        with pytest.raises(error):
            collection.delete_dataset(dataset)
        assert dataset.get_state(refresh=True) == 'DRAFT'
        assert refreshed == []

    collection.delete_dataset(dataset)
    assert dataset.get_state() == 'DEACCESSIONED'
    assert refreshed == [True]
